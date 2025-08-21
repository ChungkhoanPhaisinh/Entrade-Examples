import requests, os
from dotenv import load_dotenv

# Phải có 1 file .env trong cùng thư mục với file python này chứa mục "usernameDNSE" và "password"

load_dotenv()
username = os.getenv("usernameDNSE") # Email hoặc số điện thoại đăng kí tài khoản
password = os.getenv("password") # Mật khẩu đăng nhập tài khoản

REAL_BASE_URL = "https://services.entrade.com.vn/entrade-api"
DEMO_BASE_URL = "https://services.entrade.com.vn/papertrade-entrade-api"

class EntradeClient:
    def __init__(self, environment="real"):
        self.base_url = REAL_BASE_URL if environment == "real" else DEMO_BASE_URL
        self.environment = environment
        self.token = None
        self.trading_token = None

    def authenticate(self, email, password):
        # Sử dụng URL đăng nhập chung cho cả hai môi trường
        url = "https://services.entrade.com.vn/entrade-api/v2/auth"
        headers = {
            "accept": "*/*",
            "content-type": "application/json"
        }
        data = {
            "username": email,
            "password": password
        }
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        self.token = response.json().get("token")
        print("Authentication successful!\n")

    def get_otp(self):
        if self.environment == "demo":
            print("Demo environment: Skipping OTP step.")
            return

        url = f"{self.base_url}/otp"
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        print(response.json())  # Expected: {"status": "ok"}

    def get_trading_token(self, otp_code):
        url = f"https://services.entrade.com.vn/entrade-api/otp/trading-token"
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}",
            "otp": otp_code
        }
        response = requests.get(url, headers=headers)
        self.trading_token = response.json().get("tradingToken")
        print("Trading token obtained")

    def get_investor_info(self):
        url = f"{self.base_url}/investors/_me"
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        investor_info = response.json()
        print("Investor info:", investor_info, "\n")
        return investor_info

    def get_investor_account_info(self, investor_id):
        url = f"{self.base_url}/account_balances/{investor_id}"
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }

        response = requests.get(url, headers=headers)
        response.raise_for_status()
        print("Lấy thông tin tài khoản thành công: ", response.json(), '\n')
        return response.json()

    def get_derivative_margin_portfolios(self, investor_id):
        url = f"{self.base_url}/investors/{investor_id}/derivative_margin_portfolios"
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        portfolios = response.json()
        print("Derivative margin portfolios:", portfolios, "\n")
        return portfolios

    def get_buying_power(self, investor_id, portfolio_id, symbol, price, side = "NB"): # Same as get_investor_account_info()?
        url = f"{self.base_url}/derivative/investors/{investor_id}/ppse"
        params = {
            "bankMarginPortfolioId": portfolio_id,
            "price": price,
            "side": side,
            "symbol": symbol
        }
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        buying_power = response.json()
        print("Buying power:", buying_power, "\n")
        return buying_power

    def place_order(self, investor_id, portfolio_id, symbol, price, quantity, side = "NB"):
        url = f"{self.base_url}/derivative/orders"
        headers = {
            "accept": "*/*",
            "content-type": "application/json",
            "authorization": f"Bearer {self.token}",
            "trading-token": self.trading_token
        }
        data = {
            "bankMarginPortfolioId": portfolio_id,
            "investorId": investor_id,
            "symbol": symbol,
            "price": price,
            "orderType": "LO",
            "side": side,
            "quantity": quantity
        }
        response = requests.post(url, json=data, headers=headers)
        order_response = response.json()
        print("Order placed:", order_response,"\n")
        return order_response
    
    def get_order_list(self, investor_id, ammount = 100):
        url = f"{self.base_url}/derivative/orders"
        params = {
            "investorId": investor_id,
            "_order": "DESC",
            "_sort": "createdDate",
            "_start": 0,
            "_end": ammount
        }
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        order_book = response.json()

        print("Các lệnh hiện có:", order_book, "\n")
        return order_book['data']

    def get_pending_orders(self, investor_id, ammount = 100):
        order_book = self.get_order_list(investor_id, ammount)

        # Lọc danh sách các lệnh chờ khớp
        pending_orders = [order for order in order_book['data'] if order['orderStatus'] in ['New', 'PartiallyFilled']]

        print("Pending orders:", pending_orders, "\n")
        return pending_orders

    # https://services.entrade.com.vn/entrade-api/derivative/orders/<orderId> GET don't be in here
    def get_order(self, order_id):
        url = f"{self.base_url}/derivative/orders/{order_id}"
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        order = response.json()

        print(f"Order {order_id}:", order, "\n")
        return order

    # https://services.entrade.com.vn/entrade-api/derivative/orders/<orderId> DELETE don't be in here
    def cancel_order(self, order_id):
        url = f"{self.base_url}/derivative/orders/{order_id}"
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}",
            "trading-token": self.trading_token
        }

        response = requests.delete(url, headers=headers)
        response.raise_for_status()
        order = response.json()

        print(f"Delete order {order_id}:", order, "\n")
        return order

    def cancel_all_orders(self, investor_id):
        order_book = self.get_order_list(investor_id)

        for order in order_book:
            self.cancel_order(order['id'])

        return order_book

    # https://services.entrade.com.vn/papertrade-entrade-api/derivative/deals?_end=1000
    def get_current_deals(self, investor_id):
        url = f"{self.base_url}/derivative/deals"
        params = {
            "_start": 0,
            "_end": 1000,
            "investorId": investor_id
        }
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        current_deals = response.json()

        # Lọc danh sách các deal đang mở
        open_deals = [deal for deal in current_deals['data'] if deal['status'] == 'OPEN']

        print("Open deals:", current_deals['data'][0], "\n")
        return open_deals

    def get_derivative_info(self): # Don't see on docs?
        url = f"{self.base_url}/derivatives"
        headers = {
            "accept": "*/*",
            "authorization": f"Bearer {self.token}"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        try:
            derivatives = response.json()
            print("Derivatives info:", derivatives,"\n")
            return derivatives
        except requests.exceptions.JSONDecodeError:
            print("Error: Unable to decode JSON response")
            print("Response content:", response.text)
            return None

    def get_symbol_info(self, symbol_type):
        derivatives_info = self.get_derivative_info()
        for derivative in derivatives_info:
            if derivative["type"] == symbol_type:
                return derivative
        return None

# Example usage:
if __name__ == "__main__":
    client = EntradeClient(environment="demo")  # Thay đổi thành "real" cho môi trường tiền thật, "demo" cho môi trường tiền ảo

    client.authenticate(username, password)
    client.get_otp()
    otp_code = None
    if client.environment == "real":
        otp_code = input("Enter OTP: ")
    client.get_trading_token(otp_code)

    investor_info = client.get_investor_info()
    investor_id = investor_info["investorId"]

    client.get_order_list(investor_id)
    # investor_account_id = client.get_investor_account_info(investor_id)

    # account_info = client.get_derivative_margin_portfolios(investor_id)
    # bank_margin_portfolio_id = account_info['data'][0]['id']

    # order = client.get_order_list(investor_id)
    # order_id = order[0]["id"]

    # order_id = client.place_order(investor_id, bank_margin_portfolio_id, "VN30F2504", 1375, 5, "NB")["id"] # Đặt lệnh và lấy id lệnh đã đặt

    # client.cancel_order(order_id) # Hủy lệnh nếu cần
    # client.cancel_all_orders(investor_id)

    # client.get_current_deals(investor_id) # Nếu đã khớp được vài lệnh, có thể xem deal bằng API này

    # Get investor account information including investorAccountId and portfolioId
    # portfolios = client.get_derivative_margin_portfolios(investor_id)
    # if portfolios and portfolios.get('data'):
    #     portfolio_id = portfolios['data'][0]['id']  # Assuming we use the first portfolio ID
    #     print(f'Portfolio_id  = {portfolio_id}')
    # else:
    #     print("No portfolios found for the investor.")
    #     exit(1)

    # # Get symbol info for VN30F1M
    # symbol_type = "VN30F1M"
    # symbol_info = client.get_symbol_info(symbol_type)
    # if symbol_info:
    #     symbol = symbol_info["symbol"]
    #     basic_price = symbol_info["basicPrice"]
    #     market_price = symbol_info["marketPrice"]
    #     ceiling_price = symbol_info["ceilingPrice"]
    #     floor_price = symbol_info["floorPrice"]
    #     print(f'{symbol} {basic_price} {market_price}  {ceiling_price} {floor_price}')
    # else:
    #     print(f"Symbol with type {symbol_type} not found")
    #     exit(1)

    # quantity = 1

    # client.get_buying_power(investor_id, portfolio_id, symbol, basic_price)
    # pending_orders = client.get_order_book(investor_id)  # Adjust if necessary
    # open_deals = client.get_current_deals(investor_id)  # Adjust if necessary
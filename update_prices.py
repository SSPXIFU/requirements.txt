import requests
from bs4 import BeautifulSoup
import gspread
from google.oauth2.service_account import Credentials

# 設定 Google Sheets 權限
scopes = ["https://www.googleapis.com/auth/spreadsheets"]
# 稍後我們會將 JSON 內容存入 GitHub Secrets
creds = Credentials.from_service_account_file('service_account.json', scopes=scopes)
client = gspread.authorize(creds)

def fetch_yuyutei_data():
    url = "https://yuyu-tei.jp/sell/bs/s/bs75" # 以 BS75 為例
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    card_list = []
    # 根據 Yuyu-tei 結構抓取卡名、編號、價格
    items = soup.select('.card_unit') 
    for item in items:
        name = item.select_one('.name').text.strip()
        price = item.select_one('.price').text.replace('円', '').strip()
        stock = "有庫存" if "stk_ok" in str(item) else "缺貨"
        card_list.append([name, price, stock])
    return card_list

def update_sheet(data):
    sheet = client.open("你的試算表名稱").sheet1
    sheet.clear() # 清空舊資料
    sheet.append_row(["卡名", "價格 (円)", "庫存狀態"])
    sheet.append_rows(data)

if __name__ == "__main__":
    data = fetch_yuyutei_data()
    update_sheet(data)

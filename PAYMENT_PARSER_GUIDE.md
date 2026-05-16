# Hướng Dẫn Tính Năng Tự Động Nhận Diện Thông Tin Thanh Toán

## Tổng Quan

Webapp hiện đã có khả năng **tự động nhận diện và phân loại** thông tin thanh toán từ cột "THÔNG TIN THANH TOÁN" trong CSV hoặc từ input của người dùng.

## Các Format Được Hỗ Trợ

### 1. Thanh Toán Crypto (USDT)

#### Format 1: Đầy đủ thông tin
```
USDT - BEP20 - 0x4877889ad8150b5e680a4a597f803c98a7e6c0d1
```
**Kết quả parse:**
- Loại: Crypto
- Mạng: BEP20
- Địa chỉ ví: 0x4877889ad8150b5e680a4a597f803c98a7e6c0d1

#### Format 2: Có label
```
USDT TRC20: TYDzsYUEpvnYmQk4zGP9sWWcTEd2MiAtW6
```
**Kết quả parse:**
- Loại: Crypto
- Mạng: TRC20
- Địa chỉ ví: TYDzsYUEpvnYmQk4zGP9sWWcTEd2MiAtW6

#### Format 3: Chỉ có địa chỉ ví
```
0x4877889ad8150b5e680a4a597f803c98a7e6c0d1
```
**Kết quả parse:**
- Loại: Crypto (tự động nhận diện)
- Mạng: None (sẽ dùng BEP20 mặc định)
- Địa chỉ ví: 0x4877889ad8150b5e680a4a597f803c98a7e6c0d1

### 2. Chuyển Khoản Ngân Hàng

#### Format 1: Đầy đủ thông tin (nhiều dòng)
```
Ngân hàng Techcombank
STK: 19036220999018
Chủ TK: Nguyễn Văn A
```
**Kết quả parse:**
- Loại: Bank
- Ngân hàng: Techcombank
- Số tài khoản: 19036220999018
- Chủ tài khoản: Nguyễn Văn A

#### Format 2: Format ngắn gọn
```
VCB - 1234567890 - Trần Thị B
```
**Kết quả parse:**
- Loại: Bank
- Ngân hàng: VCB
- Số tài khoản: 1234567890
- Chủ tài khoản: Trần Thị B

#### Format 3: Với label tiếng Việt
```
Vietcombank
Số tài khoản: 0123456789
Tên: Lê Văn C
```
**Kết quả parse:**
- Loại: Bank
- Ngân hàng: Vietcombank
- Số tài khoản: 0123456789
- Chủ tài khoản: Lê Văn C

#### Format 4: Chỉ có số tài khoản
```
19036220999018
```
**Kết quả parse:**
- Loại: Bank (tự động nhận diện từ pattern số)
- Số tài khoản: 19036220999018

## Các Mạng Crypto Được Hỗ Trợ

- **BEP20** (Binance Smart Chain)
- **TRC20** (Tron)
- **ERC20** (Ethereum)
- **BTC** (Bitcoin)
- **ETH** (Ethereum)
- **BSC** (Binance Smart Chain)
- **Polygon**
- **Arbitrum**

## Các Ngân Hàng Được Hỗ Trợ

Hệ thống nhận diện các ngân hàng phổ biến tại Việt Nam:
- Vietcombank (VCB)
- Techcombank (TCB)
- ACB
- MB (MBBank)
- Sacombank
- BIDV
- Agribank
- VietinBank
- TPBank
- VPBank

## Cách Thức Hoạt Động

### Backend (Python)

1. **PaymentParser Service** (`backend/services/payment_parser.py`):
   - Sử dụng regex patterns để nhận diện các thành phần
   - Tự động phân loại loại thanh toán (crypto vs bank)
   - Extract thông tin chi tiết

2. **Database Schema**:
   Thông tin đã parse được lưu vào các cột:
   - `payment_network` - Mạng (BEP20, TRC20, etc.)
   - `payment_wallet_address` - Địa chỉ ví crypto
   - `payment_bank_name` - Tên ngân hàng
   - `payment_account_number` - Số tài khoản
   - `payment_account_holder` - Chủ tài khoản

3. **Invoice Routes**:
   - Tự động parse khi tạo invoice từ CSV
   - Tự động parse khi tạo invoice manual
   - Lưu cả raw text và parsed data

### Frontend (React)

Thông tin đã parse có thể được hiển thị trong UI với format rõ ràng hơn.

## Testing

Chạy test để kiểm tra parser:

```bash
cd backend
source venv/bin/activate
PYTHONPATH=. python3 test_payment_parser.py
```

## Ví Dụ Sử Dụng

### Từ CSV

Trong file CSV, cột "THÔNG TIN THANH TOÁN" có thể chứa:

```csv
THÔNG TIN THANH TOÁN
"USDT - BEP20 - 0x4877889ad8150b5e680a4a597f803c98a7e6c0d1"
"Vietcombank - 1234567890 - Nguyễn Văn A"
"TRC20: TYDzsYUEpvnYmQk4zGP9sWWcTEd2MiAtW6"
```

Hệ thống sẽ tự động:
1. Nhận diện loại thanh toán
2. Extract các thành phần
3. Lưu vào database
4. Hiển thị đẹp trong invoice

### Từ Manual Input

Khi người dùng nhập thủ công, họ có thể:
1. Copy/paste toàn bộ thông tin từ nguồn khác
2. Hệ thống tự động parse
3. Hiển thị preview các trường đã parse

## Lợi Ích

✅ **Tiết kiệm thời gian**: Không cần phải tách thủ công từng trường
✅ **Giảm lỗi**: Tự động nhận diện giảm thiểu lỗi nhập liệu
✅ **Linh hoạt**: Hỗ trợ nhiều format khác nhau
✅ **Dễ sử dụng**: Copy/paste là xong
✅ **Chuẩn hóa**: Dữ liệu được chuẩn hóa tự động

## Mở Rộng Trong Tương Lai

- [ ] Thêm hỗ trợ các loại crypto khác (BUSD, DAI, etc.)
- [ ] Nhận diện thêm các ngân hàng quốc tế
- [ ] Validation số tài khoản theo format từng ngân hàng
- [ ] UI component để hiển thị thông tin parsed đẹp hơn
- [ ] Auto-complete suggestions dựa trên lịch sử

## Troubleshooting

### Parser không nhận diện đúng?

1. Kiểm tra format input có khớp với các format được support
2. Đảm bảo địa chỉ ví/số tài khoản đúng định dạng
3. Thêm keywords rõ ràng hơn (VD: "USDT", "BEP20", "Ngân hàng")

### Cần thêm ngân hàng mới?

Chỉnh sửa `PAYMENT_TYPES` trong `backend/services/payment_parser.py`:

```python
PAYMENT_TYPES = {
    'bank': ['ngân hàng', 'bank', 'ACB', 'VCB', ..., 'TÊN_NGÂN_HÀNG_MỚI']
}
```

### Cần thêm mạng crypto mới?

Chỉnh sửa `CRYPTO_NETWORKS` trong `backend/services/payment_parser.py`:

```python
CRYPTO_NETWORKS = [
    'BEP20', 'TRC20', ..., 'TÊN_MẠNG_MỚI'
]
```

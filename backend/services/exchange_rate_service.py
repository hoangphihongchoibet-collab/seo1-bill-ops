"""
Exchange Rate Service - Get real-time USDT/VND exchange rate
"""
import requests
from datetime import datetime, timedelta

class ExchangeRateService:
    """Fetch real-time USDT to VND exchange rate"""

    def __init__(self):
        self.cache = {}
        self.cache_duration = timedelta(minutes=30)  # Cache for 30 minutes

    def get_usdt_to_vnd(self):
        """
        Get USDT to VND exchange rate from P2P market
        Uses Binance P2P API (most accurate for Vietnamese market)
        """
        # Check cache first
        if self._is_cache_valid():
            print(f"[Exchange Rate] Using cached P2P rate: {self.cache['rate']}")
            return self.cache['rate']

        # Try multiple methods
        rate = None

        # Method 1: Try Binance P2P (most accurate for VND)
        rate = self._get_from_binance_p2p()
        if rate:
            self._update_cache(rate, 'Binance P2P')
            return rate

        # Method 2: Try CoinGecko (fallback)
        rate = self._get_from_coingecko()
        if rate:
            self._update_cache(rate, 'CoinGecko')
            return rate

        # Method 3: Fallback to default rate
        print("[Exchange Rate] All APIs failed, using default rate: 27,500")
        return 27500.0

    def _is_cache_valid(self):
        """Check if cached rate is still valid"""
        if not self.cache:
            return False

        cached_time = self.cache.get('timestamp')
        if not cached_time:
            return False

        return datetime.now() - cached_time < self.cache_duration

    def _update_cache(self, rate, source):
        """Update cache with new rate"""
        self.cache = {
            'rate': rate,
            'timestamp': datetime.now(),
            'source': source
        }
        print(f"[Exchange Rate] Updated cache from {source}: {rate} VND")

    def _get_from_coingecko(self):
        """
        Get rate from CoinGecko API
        Endpoint: https://api.coingecko.com/api/v3/simple/price
        """
        try:
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {
                'ids': 'tether',
                'vs_currencies': 'vnd'
            }

            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()

            data = response.json()
            rate = data.get('tether', {}).get('vnd')

            if rate:
                print(f"[Exchange Rate] CoinGecko rate: {rate} VND")
                return float(rate)

        except Exception as e:
            print(f"[Exchange Rate] CoinGecko failed: {str(e)}")

        return None

    def _get_from_binance_p2p(self):
        """
        Get rate from Binance P2P API
        This is the most accurate rate for Vietnamese market
        Endpoint: https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search
        """
        try:
            url = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"

            # Request body for P2P API
            payload = {
                "asset": "USDT",
                "fiat": "VND",
                "merchantCheck": False,
                "page": 1,
                "payTypes": [],
                "publisherType": None,
                "rows": 10,
                "tradeType": "SELL",  # Get SELL price (buying USDT with VND)
                "transAmount": ""
            }

            headers = {
                'Content-Type': 'application/json'
            }

            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()

            data = response.json()

            # Get the data from response
            if data.get('success') and data.get('data'):
                ads = data['data']

                if isinstance(ads, list) and len(ads) > 0:
                    # Get first ad (usually best price)
                    first_ad = ads[0]
                    price = float(first_ad.get('adv', {}).get('price', 0))

                    if price > 0:
                        print(f"[Exchange Rate] Binance P2P rate: {price} VND")
                        return price

                # Try alternative data structure
                if isinstance(ads, dict) and 'data' in ads:
                    ad_list = ads['data']
                    if isinstance(ad_list, list) and len(ad_list) > 0:
                        first_ad = ad_list[0]
                        price = float(first_ad.get('adv', {}).get('price', 0))

                        if price > 0:
                            print(f"[Exchange Rate] Binance P2P rate: {price} VND")
                            return price

            print(f"[Exchange Rate] Binance P2P: No valid price found in response")

        except Exception as e:
            print(f"[Exchange Rate] Binance P2P failed: {str(e)}")

        return None

    def calculate_vnd_to_usdt(self, vnd_amount, exchange_rate=None):
        """
        Convert VND to USDT
        If exchange_rate is provided, use it. Otherwise fetch real-time rate.
        """
        if exchange_rate and exchange_rate > 0:
            rate = exchange_rate
            print(f"[Exchange Rate] Using CSV rate: {rate}")
        else:
            rate = self.get_usdt_to_vnd()
            print(f"[Exchange Rate] Using API rate: {rate}")

        usdt_amount = vnd_amount / rate if rate > 0 else 0

        print(f"[Exchange Rate] Converted {vnd_amount} VND -> {usdt_amount} USDT")
        return usdt_amount

    def calculate_usdt_to_vnd(self, usdt_amount, exchange_rate=None):
        """
        Convert USDT to VND
        If exchange_rate is provided, use it. Otherwise fetch real-time rate.
        """
        if exchange_rate and exchange_rate > 0:
            rate = exchange_rate
            print(f"[Exchange Rate] Using CSV rate: {rate}")
        else:
            rate = self.get_usdt_to_vnd()
            print(f"[Exchange Rate] Using API rate: {rate}")

        vnd_amount = usdt_amount * rate

        print(f"[Exchange Rate] Converted {usdt_amount} USDT -> {vnd_amount} VND")
        return vnd_amount


# Singleton instance
_exchange_rate_service = None

def get_exchange_rate_service():
    """Get singleton instance of ExchangeRateService"""
    global _exchange_rate_service
    if _exchange_rate_service is None:
        _exchange_rate_service = ExchangeRateService()
    return _exchange_rate_service

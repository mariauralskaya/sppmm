import time
import random

# Mock market prices for three pairs
market_prices = {
    'BTCUSDT': 20000,
    'ETHBTC': 0.06,
    'ETHUSDT': 1200
}

def get_ticker(symbol):
    """Simulate getting the latest ticker price with slight randomness."""
    base_price = market_prices[symbol]
    # Simulate small market fluctuations
    fluctuation = random.uniform(-0.5, 0.5)
    price = base_price + fluctuation
    print(f"[Mock] {symbol} price: {price:.2f}")
    return price

def check_arbitrage_opportunity():
    """Simulate checking for arbitrage opportunity."""
    price_btc_usdt = get_ticker('BTCUSDT')
    price_eth_btc = get_ticker('ETHBTC')
    price_eth_usdt = get_ticker('ETHUSDT')

    # Calculate potential profit in a simplified way
    arbitrage_buy = (price_btc_usdt / price_eth_btc) * price_eth_usdt

    print(f"[Mock] Calculated arbitrage value: {arbitrage_buy:.2f}")

    # Define a threshold for arbitrage opportunity
    threshold = 1.01  # 1% profit margin

    if arbitrage_buy > price_btc_usdt * threshold:
        print("Arbitrage opportunity detected: Buy BTC, convert to ETH, then to USDT")
        return 'BTC', 'ETH', 'USDT', 'buy_btc'
    elif arbitrage_buy < price_btc_usdt / threshold:
        print("Arbitrage opportunity detected: Buy USDT, convert to ETH, then to BTC")
        return 'USDT', 'ETH', 'BTC', 'buy_usdt'
    else:
        print("No arbitrage opportunity detected.")
        return None

def execute_mock_trade(action, symbol, amount):
    """Simulate executing a trade."""
    print(f"Executing {action} order for {amount:.4f} of {symbol}...")
    time.sleep(0.5)  # Simulate delay
    print(f"{action} order for {symbol} completed.")
    return True

def main():
    # Run the mock arbitrage detection multiple times
    for _ in range(5):
        print("\n--- Checking for arbitrage opportunities ---")
        opportunity = check_arbitrage_opportunity()
        if opportunity:
            base, intermediate, quote, buy_action = opportunity
            # Simulate trading amounts
            amount = 0.01  # Example amount
            # Execute trades based on opportunity
            execute_mock_trade(buy_action, base, amount)
            execute_mock_trade('Convert', intermediate, amount * 1000)  # Simplified
            execute_mock_trade('Sell', quote, amount * 1000)
        else:
            print("Waiting for next check...")
        time.sleep(2)

if __name__ == "__main__":
    main()
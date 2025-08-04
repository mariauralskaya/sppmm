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
    fluctuation = random.uniform(-0.5, 0.5)
    price = base_price + fluctuation
    print(f"[Mock] {symbol} price: {price:.2f}")
    return price

def check_arbitrage_opportunity():
    """Simulate checking for arbitrage opportunity."""
    price_btc_usdt = get_ticker('BTCUSDT')
    price_eth_btc = get_ticker('ETHBTC')
    price_eth_usdt = get_ticker('ETHUSDT')

    # Calculate the potential return if arbitrage is executed
    arbitrage_buy_value = (price_btc_usdt / price_eth_btc) * price_eth_usdt

    print(f"[Mock] Calculated arbitrage value: {arbitrage_buy_value:.2f}")

    threshold = 1.01  # 1% profit margin

    if arbitrage_buy_value > price_btc_usdt * threshold:
        print("Arbitrage opportunity detected: Buy BTC, convert to ETH, then to USDT")
        return 'BTC', 'ETH', 'USDT', 'buy_btc', price_btc_usdt, arbitrage_buy_value
    elif arbitrage_buy_value < price_btc_usdt / threshold:
        print("Arbitrage opportunity detected: Buy USDT, convert to ETH, then to BTC")
        return 'USDT', 'ETH', 'BTC', 'buy_usdt', price_btc_usdt, arbitrage_buy_value
    else:
        print("No arbitrage opportunity detected.")
        return None

def execute_mock_trade(action, symbol, amount, price):
    """Simulate executing a trade and return the resulting amount."""
    print(f"Executing {action} order for {amount:.4f} {symbol} at price {price:.2f}...")
    time.sleep(0.5)  # Simulate delay
    # For simplicity, assume no slippage and perfect execution
    if action in ['Buy', 'Sell', 'Convert']:
        result_amount = amount  # Keep the amount same for mock
    else:
        result_amount = amount
    print(f"{action} order for {symbol} completed. Result: {result_amount:.4f}")
    return result_amount

def main():
    for _ in range(5):
        print("\n--- Checking for arbitrage opportunities ---")
        opportunity = check_arbitrage_opportunity()
        if opportunity:
            base, intermediate, quote, buy_action, initial_price, final_value = opportunity
            initial_amount = 1.0  # Starting with 1 unit of base currency

            total_profit = 0  # To accumulate total profit

            # Step 1: Buy base asset
            amount_base = execute_mock_trade('Buy', base, initial_amount, initial_price)

            # Calculate profit/loss for step 1 (in terms of base currency)
            profit_step1 = amount_base - initial_amount
            print(f"Profit at step 1: {profit_step1:.4f} {base}")

            # Step 2: Convert base to intermediate
            price_intermediate = get_ticker('ETHBTC' if base != 'ETHBTC' else 'BTCUSDT')
            amount_intermediate = execute_mock_trade('Convert', intermediate, amount_base * 1000, price_intermediate)

            # Calculate profit/loss for step 2 (in terms of intermediate)
            profit_step2 = (amount_intermediate / 1000) - amount_base
            print(f"Profit at step 2: {profit_step2:.4f} {intermediate}")

            # Step 3: Convert intermediate to quote
            price_final = get_ticker('ETHUSDT' if quote == 'USDT' else 'BTCUSDT')
            final_amount = execute_mock_trade('Sell', quote, amount_intermediate, price_final)

            # Calculate profit/loss for step 3 (in terms of quote currency)
            profit_step3 = final_amount - initial_amount
            print(f"Profit at step 3: {profit_step3:.4f} {quote}")

            total_profit = final_amount - initial_amount
            print(f"\nTotal profit from arbitrage cycle: {total_profit:.4f} {quote}")
        else:
            print("Waiting for next check...")
        time.sleep(2)

if __name__ == "__main__":
    main()
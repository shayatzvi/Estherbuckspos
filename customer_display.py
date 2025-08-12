# This script is a simple customer-facing display.
# It reads order data from a JSON file and displays it in real-time.

import json
import os
import time

# The file path for reading order data
DATA_FILE = 'display_data.json'

def clear_screen():
    """
    Clears the command line screen.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

def format_price(price):
    """
    Formats a number as a currency string.
    """
    return f"${price:.2f}"

def main():
    """
    Main loop to read and display order data.
    """
    print("Starting customer display...")
    while True:
        clear_screen()
        print("=" * 50)
        print(" " * 17 + "CUSTOMER DISPLAY")
        print("=" * 50)

        # Check if the data file exists and has content
        if not os.path.exists(DATA_FILE) or os.stat(DATA_FILE).st_size == 0:
            print("\nWaiting for an order...")
        else:
            try:
                with open(DATA_FILE, 'r') as f:
                    order = json.load(f)
                    
                    if not order or not order.get('items'):
                        print("\nOrder is empty...")
                    else:
                        print(f"\nOrder ID: {order['id']}")
                        if order['settings']['mode'] == 'restaurant' and order['table_number']:
                            print(f"Table: {order['table_number']}")
                        print("\nItems:")
                        print("-" * 50)
                        for item in order['items']:
                            print(f"  {item['name']:<25} x{item['quantity']:<3} {format_price(item['subtotal']):>10}")
                        print("-" * 50)
                        print(f"Total: {format_price(order['total']):>43}")

                        if order['payment']['status'] == 'paid':
                            print("\n--- PAYMENT RECEIVED ---")
                            print(f"Payment Type: {order['payment']['type'].upper()}")
                            print(f"Thank you for your business!")
                            print("=" * 50)
                        else:
                            print("\n(Payment is pending)")

            except (json.JSONDecodeError, FileNotFoundError):
                print("\nError reading order data. Waiting for an update...")
        
        # Wait a moment before checking for updates again
        time.sleep(1)

if __name__ == "__main__":
    main()

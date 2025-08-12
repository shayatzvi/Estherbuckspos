# A simple command-line Point of Sale (POS) system.
# This script manages products, takes orders, handles payments,
# and saves all data to a JSON file for persistence.

import json
import os
import uuid
from datetime import datetime
import time # Added the time module to fix the error

# Define the file path for data storage
DATA_FILE = 'pos_data.json'
DISPLAY_FILE = 'display_data.json' # New file for the customer display

# --- Data Management and Persistence ---

def load_data():
    """
    Loads application data from the JSON file.
    Returns a dictionary with products, orders, and settings.
    If the file doesn't exist, it returns an initial data structure.
    """
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                data = json.load(f)
                return data
            except json.JSONDecodeError:
                print("Error: The data file is corrupted. Starting with fresh data.")
                return initialize_data()
    else:
        return initialize_data()

def initialize_data():
    """
    Creates and returns the initial data structure for the POS system.
    """
    return {
        'products': {},  # Stores products with a unique ID as key
        'orders': {},    # Stores orders with a unique ID as key
        'settings': {
            'mode': 'retail',  # 'retail' or 'restaurant'
        },
        'sales_report': {
            'total_revenue': 0.0,
            'cash_payments': 0.0,
            'check_payments': 0.0,
        }
    }

def save_data(data):
    """
    Saves the application data to the JSON file.
    """
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

# --- UI and Helper Functions ---

def clear_screen():
    """
    Clears the command line screen for a cleaner user experience.
    """
    os.system('cls' if os.name == 'nt' else 'clear')

def format_price(price):
    """
    Formats a number as a currency string.
    """
    return f"${price:.2f}"
    
def update_display(order, data):
    """
    Writes the current order state to the display file.
    """
    display_data = {
        'id': order['id'],
        'items': order['items'],
        'total': order['total'],
        'payment': order['payment'],
        'settings': data['settings'],
        'table_number': order.get('table_number', None)
    }
    with open(DISPLAY_FILE, 'w') as f:
        json.dump(display_data, f, indent=4)

def clear_display():
    """
    Clears the display file.
    """
    if os.path.exists(DISPLAY_FILE):
        with open(DISPLAY_FILE, 'w') as f:
            f.write('')

# --- Main Program Logic ---

def main_menu(data):
    """
    Displays the main menu and handles user input.
    """
    clear_display() # Clear the display file on startup
    while True:
        clear_screen()
        print("=" * 50)
        print(" " * 15 + "SIMPLE COMMAND LINE POS")
        print("=" * 50)
        print("\nMode: " + data['settings']['mode'].upper())
        print("\n[1] Manage Products")
        print("[2] Take New Order")
        print("[3] View & Manage Orders")
        print("[4] View Sales Report")
        print("[5] Settings")
        print("[0] Exit")
        print("-" * 50)

        choice = input("Enter your choice: ")

        if choice == '1':
            manage_products(data)
        elif choice == '2':
            take_order(data)
        elif choice == '3':
            view_orders(data)
        elif choice == '4':
            view_sales_report(data)
        elif choice == '5':
            settings(data)
        elif choice == '0':
            print("Exiting. Thank you!")
            save_data(data)
            break
        else:
            print("Invalid choice. Please try again.")
            input("Press Enter to continue...")

# --- Product Management ---

def manage_products(data):
    """
    Sub-menu for managing products (add, edit, delete).
    """
    while True:
        clear_screen()
        print("=" * 50)
        print(" " * 17 + "PRODUCT MANAGEMENT")
        print("=" * 50)
        print("\n[1] View All Products")
        print("[2] Add New Product")
        print("[3] Edit a Product")
        print("[4] Delete a Product")
        print("[0] Back to Main Menu")
        print("-" * 50)
        choice = input("Enter your choice: ")

        if choice == '1':
            view_all_products(data)
        elif choice == '2':
            add_product(data)
        elif choice == '3':
            edit_product(data)
        elif choice == '4':
            delete_product(data)
        elif choice == '0':
            break
        else:
            print("Invalid choice.")
        input("Press Enter to continue...")

def view_all_products(data):
    """
    Displays all products in a formatted list.
    """
    clear_screen()
    print("=" * 50)
    print(" " * 17 + "ALL PRODUCTS")
    print("=" * 50)
    if not data['products']:
        print("No products found.")
        return

    print(f"{'ID':<8} {'Name':<25} {'Price':<10}")
    print("-" * 50)
    for prod_id, prod in data['products'].items():
        print(f"{prod_id:<8} {prod['name']:<25} {format_price(prod['price']):<10}")

def add_product(data):
    """
    Prompts the user for product details and adds it to the system.
    """
    clear_screen()
    print("=" * 50)
    print(" " * 18 + "ADD NEW PRODUCT")
    print("=" * 50)
    prod_id = input("Enter product ID: ")
    # Check if the product ID is empty or already in use
    if not prod_id:
        print("Product ID cannot be empty.")
        return
    if prod_id in data['products']:
        print(f"Error: A product with ID '{prod_id}' already exists. Please choose a different ID.")
        return

    name = input("Enter product name: ")
    try:
        price = float(input("Enter product price: "))
        if price < 0:
            raise ValueError
        data['products'][prod_id] = {'name': name, 'price': price}
        save_data(data)
        print(f"Product '{name}' added successfully with ID '{prod_id}'.")
    except ValueError:
        print("Invalid price. Please enter a valid number.")

def edit_product(data):
    """
    Allows the user to edit an existing product's details.
    """
    view_all_products(data)
    prod_id = input("\nEnter the ID of the product to edit: ")
    if prod_id in data['products']:
        product = data['products'][prod_id]
        print(f"Editing product: {product['name']} ({format_price(product['price'])})")
        new_name = input(f"Enter new name (current: {product['name']}): ")
        new_price_str = input(f"Enter new price (current: {format_price(product['price'])}): ")
        
        if new_name:
            product['name'] = new_name
        if new_price_str:
            try:
                new_price = float(new_price_str)
                if new_price >= 0:
                    product['price'] = new_price
                else:
                    print("Price cannot be negative. Price not updated.")
            except ValueError:
                print("Invalid price. Price not updated.")
        
        save_data(data)
        print("Product updated successfully.")
    else:
        print("Product ID not found.")

def delete_product(data):
    """
    Deletes a product from the system.
    """
    view_all_products(data)
    prod_id = input("\nEnter the ID of the product to delete: ")
    if prod_id in data['products']:
        del data['products'][prod_id]
        save_data(data)
        print("Product deleted successfully.")
    else:
        print("Product ID not found.")

# --- Order Management ---

def take_order(data):
    """
    Guides the user through creating a new order.
    """
    clear_screen()
    print("=" * 50)
    print(" " * 19 + "TAKE NEW ORDER")
    print("=" * 50)
    
    if not data['products']:
        print("Cannot take an order. Please add products first.")
        input("Press Enter to continue...")
        return
    
    current_order = {
        'id': str(uuid.uuid4())[:8],
        'items': [],
        'total': 0.0,
        'status': 'pending',
        'payment': {'status': 'unpaid', 'type': None, 'amount': 0.0},
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    if data['settings']['mode'] == 'restaurant':
        table_number = input("Enter table number (optional): ")
        current_order['table_number'] = table_number
    
    while True:
        view_all_products(data)
        print("\nCurrent Order:")
        if current_order['items']:
            for item in current_order['items']:
                print(f"  - {item['name']} x{item['quantity']} ({format_price(item['subtotal'])})")
        print(f"Total: {format_price(current_order['total'])}")
        
        update_display(current_order, data) # Update the display file with the current order

        prod_id = input("\nEnter product ID to add (or 'done' to finish, 'cancel' to abort): ")
        if prod_id.lower() == 'done':
            if current_order['items']:
                process_payment(data, current_order)
            else:
                print("Order is empty. Cancelling order.")
            clear_display()
            break
        elif prod_id.lower() == 'cancel':
            print("Order cancelled.")
            clear_display()
            break
        
        if prod_id in data['products']:
            try:
                quantity = int(input(f"Enter quantity for {data['products'][prod_id]['name']}: "))
                if quantity <= 0:
                    raise ValueError
                
                product = data['products'][prod_id]
                subtotal = product['price'] * quantity
                
                # Check if the product is already in the order
                found = False
                for item in current_order['items']:
                    if item['id'] == prod_id:
                        item['quantity'] += quantity
                        item['subtotal'] += subtotal
                        found = True
                        break
                
                if not found:
                    current_order['items'].append({
                        'id': prod_id,
                        'name': product['name'],
                        'price': product['price'],
                        'quantity': quantity,
                        'subtotal': subtotal
                    })
                
                current_order['total'] += subtotal
                
            except ValueError:
                print("Invalid quantity. Please enter a positive integer.")
        else:
            print("Product ID not found.")
            
def process_payment(data, order):
    """
    Handles payment for a given order.
    """
    clear_screen()
    print("=" * 50)
    print(" " * 19 + "PROCESS PAYMENT")
    print("=" * 50)
    
    print(f"Order ID: {order['id']}")
    print(f"Order Total: {format_price(order['total'])}")
    
    print("\nSelect Payment Method:")
    print("[1] Cash")
    print("[2] Check")
    
    payment_choice = input("Enter your choice: ")
    
    if payment_choice == '1':
        order['payment']['type'] = 'cash'
        order['payment']['status'] = 'paid'
        order['payment']['amount'] = order['total']
        data['sales_report']['cash_payments'] += order['total']
        data['sales_report']['total_revenue'] += order['total']
        order['status'] = 'completed'
        print("Payment received. Order marked as completed.")
        
    elif payment_choice == '2':
        order['payment']['type'] = 'check'
        order['payment']['status'] = 'paid'
        order['payment']['amount'] = order['total']
        data['sales_report']['check_payments'] += order['total']
        data['sales_report']['total_revenue'] += order['total']
        order['status'] = 'completed'
        print("Payment received. Order marked as completed.")
        
    else:
        print("Invalid payment choice. Payment status remains 'unpaid'.")
    
    data['orders'][order['id']] = order
    save_data(data)
    
    # Update the display one last time to show payment status
    update_display(order, data)
    time.sleep(5) # Let the display show the final message for a few seconds
    clear_display() # Clear the display for the next order
    
    input("Press Enter to continue...")

def view_orders(data):
    """
    Displays all orders and provides options to manage them.
    """
    while True:
        clear_screen()
        print("=" * 50)
        print(" " * 19 + "VIEW ALL ORDERS")
        print("=" * 50)
        if not data['orders']:
            print("No orders found.")
            input("Press Enter to continue...")
            return

        print(f"{'ID':<10} {'Total':<10} {'Status':<15} {'Payment Status':<15} {'Time'}")
        print("-" * 50)
        for order_id, order in data['orders'].items():
            payment_status = order['payment']['status']
            if payment_status == 'paid':
                payment_status += f" ({order['payment']['type']})"
            
            print(f"{order_id:<10} {format_price(order['total']):<10} {order['status'].upper():<15} {payment_status:<15} {order['timestamp']}")
        
        print("\n[1] Update Order Status")
        print("[0] Back to Main Menu")
        print("-" * 50)

        choice = input("Enter your choice: ")
        if choice == '1':
            update_order_status(data)
        elif choice == '0':
            break
        else:
            print("Invalid choice.")
            input("Press Enter to continue...")

def update_order_status(data):
    """
    Allows the user to change an order's status (e.g., pending, completed).
    """
    order_id = input("Enter the ID of the order to update: ")
    if order_id in data['orders']:
        order = data['orders'][order_id]
        print(f"Current status for Order {order_id}: {order['status'].upper()}")
        print("Select new status:")
        print("[1] pending")
        print("[2] completed")
        print("[3] cancelled")
        choice = input("Enter new status (1/2/3): ")
        
        status_map = {'1': 'pending', '2': 'completed', '3': 'cancelled'}
        if choice in status_map:
            order['status'] = status_map[choice]
            save_data(data)
            print("Order status updated successfully.")
        else:
            print("Invalid choice. Status not updated.")
    else:
        print("Order ID not found.")
    input("Press Enter to continue...")

def view_sales_report(data):
    """
    Displays a simple sales report.
    """
    clear_screen()
    print("=" * 50)
    print(" " * 18 + "SALES REPORT")
    print("=" * 50)
    report = data['sales_report']
    print(f"Total Revenue: {format_price(report['total_revenue'])}")
    print(f"Payments by Cash: {format_price(report['cash_payments'])}")
    print(f"Payments by Check: {format_price(report['check_payments'])}")
    print("-" * 50)
    input("Press Enter to continue...")

# --- Settings ---

def settings(data):
    """
    Allows the user to change application settings, like the mode.
    """
    clear_screen()
    print("=" * 50)
    print(" " * 21 + "SETTINGS")
    print("=" * 50)
    print("\n[1] Change Mode (Current: " + data['settings']['mode'].upper() + ")")
    print("[0] Back to Main Menu")
    print("-" * 50)
    
    choice = input("Enter your choice: ")
    if choice == '1':
        new_mode = input("Enter new mode ('retail' or 'restaurant'): ").lower()
        if new_mode in ['retail', 'restaurant']:
            data['settings']['mode'] = new_mode
            save_data(data)
            print(f"Mode changed to '{new_mode}'.")
        else:
            print("Invalid mode.")
    elif choice == '0':
        return
    else:
        print("Invalid choice.")
    input("Press Enter to continue...")

# --- Main Entry Point ---

if __name__ == "__main__":
    app_data = load_data()
    main_menu(app_data)

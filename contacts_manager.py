import json
import re
import csv
from datetime import datetime

# ==========================================
# 1. CORE DATA STRUCTURE & STORAGE
# ==========================================
# File path for data persistence
DATA_FILE = "contacts_data.json"

def load_from_file():
    """Loads contacts from a JSON file on startup. Returns an empty dict if file not found."""
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_to_file(contacts):
    """Saves the current contacts dictionary to a JSON file."""
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(contacts, f, indent=4)
        print(f"✓ Contacts saved to {DATA_FILE}")
    except Exception as e:
        print(f"✗ Error saving contacts: {e}")

# ==========================================
# 2. HELPER VALIDATION FUNCTIONS
# ==========================================
def validate_phone(phone):
    """
    Validates phone format by stripping non-digits.
    Accepts international formats containing 10-15 digits.
    """
    digits = re.sub(r'\D', '', phone)
    if 10 <= len(digits) <= 15:
        return True, digits
    return False, None

def validate_email(email):
    """Validates an email address using a standard regex pattern."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True
    return False

# ==========================================
# 3. CRUD & ADVANCED OPERATIONS
# ==========================================
def add_contact(contacts):
    """Adds a new unique contact to the system with data validation."""
    print("\n--- ADD NEW CONTACT ---")
    
    # 1. Get unique Name
    while True:
        name = input("Enter contact name: ").strip()
        if not name:
            print("Name cannot be empty!")
            continue
        if name in contacts:
            print(f"Contact '{name}' already exists!")
            choice = input("Do you want to update instead? (y/n): ").strip().lower()
            if choice == 'y':
                return update_contact(contacts, name)
            else:
                return contacts
        break

    # 2. Get and validate Phone Number
    while True:
        phone = input("Enter phone number: ").strip()
        is_valid, cleaned_phone = validate_phone(phone)
        if is_valid:
            break
        print("Invalid phone number! Please enter 10-15 digits.")

    # 3. Get and validate optional Email
    while True:
        email = input("Enter email (optional, press Enter to skip): ").strip()
        if not email:
            email_val = None
            break
        if validate_email(email):
            email_val = email
            break
        print("Invalid email format!")

    # 4. Get remaining optional metrics
    address = input("Enter address (optional): ").strip()
    address_val = address if address else None
    
    group = input("Enter group (friends/work/family/other): ").strip().lower()
    if group not in ['friends', 'work', 'family', 'other']:
        group = 'other'

    # Store formatted entry inside nested structure
    current_time = datetime.now().isoformat()
    contacts[name] = {
        "phone": cleaned_phone,
        "email": email_val,
        "address": address_val,
        "group": group,
        "created_at": current_time,
        "updated_at": current_time
    }
    
    print(f"✓ Contact '{name}' added successfully!")
    save_to_file(contacts)
    return contacts

def search_contacts(contacts, search_term=None):
    """Searches contacts by name using case-insensitive partial matching."""
    if not search_term:
        search_term = input("Enter name to search: ").strip()
        
    search_term = search_term.lower()
    results = {}
    
    for name, info in contacts.items():
        if search_term in name.lower():
            results[name] = info
            
    return results

def search_by_phone(contacts):
    """Searches contacts by matching partial or whole phone numbers."""
    search_term = input("Enter phone number to search: ").strip()
    results = {}
    
    for name, info in contacts.items():
        if search_term in info['phone']:
            results[name] = info
            
    return results

def display_search_results(results):
    """Formats and prints an isolated collection of search results cleanly."""
    if not results:
        print("No contacts found.")
        return

    print(f"\nFound {len(results)} contact(s):")
    print("-" * 50)
    for i, (name, info) in enumerate(results.items(), 1):
        print(f"{i}. {name}")
        print(f"   📞 Phone: {info['phone']}")
        if info['email']:
            print(f"   📧 Email: {info['email']}")
        if info['address']:
            print(f"   📍 Address: {info['address']}")
        print(f"   👥 Group: {info['group'].capitalize()}")
        print()

def display_all_contacts(contacts):
    """Displays all saved contacts using structural formatting matching requirements."""
    if not contacts:
        print("\n--- NO CONTACTS AVAILABLE ---")
        return

    print(f"\n--- ALL CONTACTS ({len(contacts)} total) ---")
    print("-" * 50)
    for name, info in contacts.items():
        print(f"👤 {name}")
        print(f"   📞 {info['phone']}")
        if info['email']:
            print(f"   📧 {info['email']}")
        if info['address']:
            print(f"   📍 {info['address']}")
        print(f"   👥 {info['group'].capitalize()}")
        print("-" * 30)

def update_contact(contacts, name=None):
    """Updates fields of an existing contact explicitly chosen by the user."""
    print("\n--- UPDATE CONTACT ---")
    if not name:
        name = input("Enter the exact contact name to update: ").strip()

    if name not in contacts:
        print("Contact not found.")
        return contacts

    info = contacts[name]
    print(f"Updating details for '{name}'. Press Enter to keep existing values.")

    # Update Phone
    phone = input(f"Phone [{info['phone']}]: ").strip()
    if phone:
        while True:
            is_valid, cleaned_phone = validate_phone(phone)
            if is_valid:
                info['phone'] = cleaned_phone
                break
            print("Invalid phone format! Enter 10-15 digits.")
            phone = input(f"Phone [{info['phone']}]: ").strip()
            if not phone:
                break

    # Update Email
    email = input(f"Email [{info['email'] or 'None'}]: ").strip()
    if email:
        while True:
            if validate_email(email):
                info['email'] = email
                break
            print("Invalid email format!")
            email = input(f"Email [{info['email'] or 'None'}]: ").strip()
            if not email:
                break

    # Update Address
    address = input(f"Address [{info['address'] or 'None'}]: ").strip()
    if address:
        info['address'] = address

    # Update Group
    group = input(f"Group [{info['group']} - friends/work/family/other]: ").strip().lower()
    if group in ['friends', 'work', 'family', 'other']:
        info['group'] = group

    info['updated_at'] = datetime.now().isoformat()
    contacts[name] = info
    print(f"✓ Contact '{name}' updated successfully!")
    save_to_file(contacts)
    return contacts

def delete_contact(contacts):
    """Removes a targeted contact entry with an intentional confirmation step."""
    print("\n--- DELETE CONTACT ---")
    name = input("Enter the exact contact name to delete: ").strip()

    if name not in contacts:
        print("Contact not found.")
        return contacts

    confirm = input(f"Are you sure you want to delete '{name}'? (y/n): ").strip().lower()
    if confirm == 'y':
        del contacts[name]
        print(f"✓ Contact '{name}' deleted successfully.")
        save_to_file(contacts)
    else:
        print("Deletion canceled.")
        
    return contacts

def export_to_csv(contacts):
    """Exports structured database dictionary flat into clear rows inside a .csv file."""
    csv_file = "contacts_export.csv"
    if not contacts:
        print("No contacts to export.")
        return

    try:
        with open(csv_file, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Phone", "Email", "Address", "Group", "Created At", "Updated At"])
            for name, info in contacts.items():
                writer.writerow([
                    name, 
                    info['phone'], 
                    info['email'] or "", 
                    info['address'] or "", 
                    info['group'], 
                    info['created_at'], 
                    info['updated_at']
                ])
        print(f"✓ Contacts successfully exported to {csv_file}")
    except Exception as e:
        print(f"✗ Error exporting to CSV: {e}")

def view_statistics(contacts):
    """Calculates metadata analytics regarding totals, dynamic groupings, and active updates."""
    print("\n--- CONTACT STATISTICS ---")
    total_contacts = len(contacts)
    print(f"Total Contacts: {total_contacts}")

    # Group counts
    group_counts = {'friends': 0, 'work': 0, 'family': 0, 'other': 0}
    recent_updates = 0
    now = datetime.now()

    for info in contacts.values():
        # Count groups safely
        g = info.get('group', 'other')
        group_counts[g] = group_counts.get(g, 0) + 1
        
        # Calculate recent updates (last 7 days)
        try:
            updated_time = datetime.fromisoformat(info['updated_at'])
            if (now - updated_time).days <= 7:
                recent_updates += 1
        except Exception:
            pass

    print("\nContacts By Group:")
    for group, count in group_counts.items():
        print(f" - {group.capitalize()}: {count} contact(s)")
        
    print(f"\nRecently Updated (last 7 days): {recent_updates}")

# ==========================================
# 4. MAIN USER INTERFACE LOOP
# ==========================================
def main_menu():
    """Initializes the main interactive control console interface environment."""
    contacts = load_from_file()
    
    if not contacts:
        print("\n=============================================")
        print("  CONTACT MANAGEMENT SYSTEM")
        print("=============================================")
        print("✓ No existing contacts file found. Starting fresh.")

    while True:
        print("\n=============================================")
        print("                  MAIN MENU                  ")
        print("=============================================")
        print("1. Add New Contact")
        print("2. Search Contact (By Name)")
        print("3. Search Contact (By Phone)")
        print("4. Update Contact")
        print("5. Delete Contact")
        print("6. View All Contacts")
        print("7. Export to CSV")
        print("8. View Statistics")
        print("9. Exit")
        print("=============================================")
        
        choice = input("Enter your choice (1-9): ").strip()
        
        if choice == '1':
            contacts = add_contact(contacts)
        elif choice == '2':
            results = search_contacts(contacts)
            display_search_results(results)
        elif choice == '3':
            results = search_by_phone(contacts)
            display_search_results(results)
        elif choice == '4':
            contacts = update_contact(contacts)
        elif choice == '5':
            contacts = delete_contact(contacts)
        elif choice == '6':
            display_all_contacts(contacts)
        elif choice == '7':
            export_to_csv(contacts)
        elif choice == '8':
            view_statistics(contacts)
        elif choice == '9':
            # Perform a final cleanup check-point save before closing application loop interface execution safely
            save_to_file(contacts)
            print("\nThank you for using Contact Management System!")
            break
        else:
            print("Invalid input choice! Please select an option from 1 to 9.")

if __name__ == "__main__":
    main_menu()
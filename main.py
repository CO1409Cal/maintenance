import maintenance as m
import helperfunctions as h

h = h.HelperFunctions
maintenance = m.Maintenance

def login():
    settings = h.read_file("settings.json")

    username = h.reinput("str", "Enter account username: ")
    
    for account in settings["accounts"]:
        if account["username"] == username:
            account_password = account["password"]
            password = h.reinput("str", "Enter account password :", check=h.one_of(account_password))

            if account_password == password:
                print("Login successful")
                menu(account["role"])
            else: print("Login failed: Incorrect password")
    else: print("Account does not exist")
    return account["role"]


def menu(permission_level): #Todo: access control, settings
    while True:
        print("Welcome to the Maintenance Menu")
        print("1. View Maintenance Tasks")
        print("2. Add Maintenance Task")
        print("3. Update Maintenance Task")
        print("4. Delete Maintenance Task")
        print("5. Exit")

        choice = input("Enter your choice: ")
        maintenance.automatic_maintenance(maintenance)
        if choice == '1':
            maintenance.display_task()
        elif choice == '2':
            maintenance.create_task(maintenance)
        elif choice == '3':
            maintenance.modify_task()
        elif choice == '4':
            if permission_level == "admin":
                maintenance.delete_task()
            else: 
                print("Incorrect permission levels")
                input("Press Enter to return to the menu.... ")
            
        elif choice == '5':
            print("Exiting the program.")
            exit()
        else:
            print("Invalid choice. Please try again.")
            menu(permission_level)

def main():
    login()

if __name__ == "__main__":
    main()
import random
import sys
import textwrap
import requests
import subprocess
import pathlib
import time

# Get the directory containing main.py
servers = []
Root = pathlib.Path(__file__).resolve().parent.parent
MicroservicesDir = Root / "Project Microservices"

# Location of the microservices
DatabaseDir = MicroservicesDir / "Runtime-Database_Microservice"
SearchMS = MicroservicesDir / "Data-Searcher_Microservice" / "server.py"
SortMS = MicroservicesDir / "Data-Sorter_Microservice" / "server.py"
WeightSelectMS = MicroservicesDir / "Weighted-Select_Microservice" / "server.py"


currKey = 1
DatabaseURL = "http://127.0.0.1:5001/items"
SearchURL = "http://127.0.0.1:5189/search"
SortURL = "http://127.0.0.1:5089/sort"
WeightSelectURL = "http://127.0.0.1:5289/random/weighted"


# Constants for loot categories and rarities
CATEGORIES = ["Weapon", "Armor", "Accessory"]
RARITIES = ["Common", "Uncommon", "Rare", "Epic", "Legendary"]
LOW_RARITY_MODIFIERS = ['Rusty', 'Worn', 'Old', 'Dull', 'Cracked', 'Wooden']
MID_RARITY_MODIFIERS = ['Silver', 'Golden', 'Bronze', 'Crystal', 'Obsidian', 'Iron', 'Steel']
HIGH_RARITY_MODIFIERS = [
                          {"name": "Embersteel",
                          "description": "forged in the heart of a volcano, causing it to radiate heat and power.",
                          "bonus": {"Damage": 10},
                          "trait": "Fire Affinity"},

                         {"name": "Shadowfang",
                          "description": "imbued with the essence of darkness, allowing it to strike fear into the hearts of enemies.",
                          "bonus": {"Damage": 15},
                          "trait": "Stealth Enhancement"},

                         {"name": "Stormbreaker",
                          "description": "imbued with the power of storms, causing it to vibrate with electricity.",
                          "bonus": {"Damage": 10, "Defense": 15},
                          "trait": "Lightning Affinity"},

                         {"name": "Frostwood",
                          "description": "carved from the heart of an ancient glacier, providing insulation and strength.",
                          "bonus": {"Defense": 20},
                          "trait": "Ice Affinity"},

                         {"name": "Stoneheart",
                          "description": "crafted from the hardest stone, making it incredibly durable and resistant to damage.",
                          "bonus": {"Defense": 5, "Durability": 15},
                          "trait": None},

                         {"name": "Blazing",
                          "description": "enchanted with the essence of fire, causing it to emit intense heat and flames.",
                          "bonus":{},
                          "trait": "Burns nearby foes"}
                         ]


# Function to display the main menu header
def MainMenuHeader():
    print("\n--------------------------------------------\n")
    print("               Loot Generator               ")
    print("\n--------------------------------------------\n")
    
    print("Welcome to the random loot generator!\n")
    print("Generate fantasy items for your game or use")
    print("random generation to discover unexpected loot.\n")
    
    print("To generate an item:")
    print("   1. Choose a loot category")
    print("   2. Review the generated item")
    print("   3. Save, discard, or return to the menu")


# Function to display the main menu options
def MainMenu():
    print("\n--------------------------------------------\n")
    
    print("   1. Choose a Category")
    print("   2. Generate Random Loot")
    print("   3. View Saved Items")
    print("   4. Exit\n")
    
    print("Select an option (1-4): ", end="")


# Function to display the category selection menu
def ChooseCategory():
    print("\n--------------------------------------------\n")

    print("Choose a loot category to generate, or Random")
    print("to let the generator choose for you.\n")

    print("   1. Weapon")
    print("   2. Armor")
    print("   3. Accessory")
    print("   4. Random")
    print("   5. Return to Main Menu\n")

    print("Select an option (1-5): ", end="")


# Function to display the generated loot header
def GeneratedLootHeader():
    print("\n--------------------------------------------\n")
    print("               Generated Loot")
    print("\n--------------------------------------------\n")


# Function to display the generated loot details
def LootSummary(name, type, rarity, stat, statType, durability):
    print(f"Name: {name}")
    print(f"Type: {type}")
    print(f"Rarity: {rarity}\n")

    print(f"{statType}: {stat}")
    print(f"Durability: {durability}")


# View an expanded description of the item
def ViewDescription(name, lootCategory, rarity, stat, statType, durability, trait, description):
    GeneratedLootHeader()
    print(f"Name: {name}")
    print(f"Type: {lootCategory}")
    print(f"Rarity: {rarity}\n")

    print(f"{statType}: {stat}")
    print(f"Durability: {durability}\n")

    print("Description:")
    print(textwrap.fill(description, width=45))
    if trait:
        print(trait)

    print("\nPress enter to return...", end='')
    input() # Wait for user to press enter


# Function to display the loot options menu
def LootOptions(saved, category):
    # Customize messages for whether it's saved
    savedMessage = " (Already Saved)" if saved else ""
    notSavedMessage = " (Item Not Saved)" if not saved else ""

    print("\n--------------------------------------------\n")

    print("   1. View Description")
    print(f"   2. Save Item{savedMessage}")
    print(f"   3. Generate Another ({category}){notSavedMessage}")
    print(f"   4. Choose Another Category{notSavedMessage}")
    print(f"   5. Return to Main Menu{notSavedMessage}\n")

    print("Select an option (1-5): ", end="")


# Function to generate random loot based on the selected category
def GenerateLoot(category):
    rarity = CallMicroservice(WeightSelectURL, "Weighted Select",
                                jsonData={"items": RARITIES,
                                          "weights": [5,4,3,2,1]},
                                          method="POST")

    if rarity is None:
        print("\nCould not connect to the Weighted Select microservice.")
        return None, None, None, None, None, None, None

    # Determine the type and stat type based on the category
    if category == "Weapon":
        types = ["Sword", "Axe", "Bow", "Dagger"]
        statType = "Damage"
    elif category == "Armor":
        types = ["Helmet", "Chestplate", "Leggings", "Boots"]
        statType = "Defense"
    else:  # Accessory
        types = ["Ring", "Amulet", "Bracelet"]
        statType = random.choice(["Damage", "Defense"])

    # Determine stat modifier based on rarity
    if rarity == "Common":
        modifier = random.choice(LOW_RARITY_MODIFIERS)
        statModifier = 0.25
    elif rarity == "Uncommon":
        modifier = random.choice(MID_RARITY_MODIFIERS)
        statModifier = 0.5
    elif rarity == "Rare":
        modifier = random.choice(MID_RARITY_MODIFIERS)
        statModifier = 0.75
    elif rarity == "Epic":
        modifier = random.choice(HIGH_RARITY_MODIFIERS)
        statModifier = 1.0
    else:  # Legendary
        modifier = random.choice(HIGH_RARITY_MODIFIERS)
        statModifier = 1.5

    # Generate the base stats for the loot item
    itemType = random.choice(types)
    stat = int(random.randint(50, 100) * statModifier)
    durability = int(random.randint(50, 100) * statModifier)

    # Determine the appropriate article ("A" or "An") based on the first letter of the item type, or none if plural
    article = "An " if itemType[0].lower() in "aeiou" else "A "
    article = "" if itemType[-1].lower() == "s" else article

    # If the rarity is Epic or Legendary, use the modifier's name and description, and apply bonus stats
    if rarity in ["Epic", "Legendary"]:
        name = f"{modifier['name']} {itemType}"
        traits = []

        # Apply bonus stats from the modifier to the base stats
        for modName, modValue in modifier["bonus"].items():
            if modName == "Durability":
                durability += modValue
                traits.append(f"Durability +{modValue}")

            elif modName == statType:
                stat += modValue
                traits.append(f"{modName} +{modValue}")

        # Generate the description and trait based on the modifier
        itemType = itemType.lower() if itemType[-1].lower() != "s" else itemType
        description = f"{article}{itemType} {modifier['description']}"

        if modifier["trait"]:
            traits.append(modifier["trait"])

        # Format the traits into a single string, or set to None if there are no traits
        trait = ", ".join(traits) if traits else None
        trait = f"{modifier['name']}: {trait}" if trait else None

    # If the rarity is Common, Uncommon, or Rare, generate the apropriate name and description based on the modifier
    else:
        name = f"{modifier} {itemType}"
        trait = None
        if rarity in ["Uncommon", "Rare"]:
            itemType = itemType.lower() if itemType[-1].lower() != "s" else itemType
            description = f"{article}{itemType} forged from {modifier}."
        else: # Common
            article = "An " if modifier.lower() in "aeiou" else "A "
            article = "" if itemType[-1].lower() == "s" else article
            modifier = modifier.lower() if itemType[-1].lower() != "s" else modifier
            description = f"{article}{modifier} {itemType.lower()}, barely usable."

    return name, rarity, statType, stat, description, durability, trait


# Function to make sure users are certain before double saving or exiting without saving
def checkSure(message):
    choice = 0

    print("\n" + textwrap.fill(message, width=45))

    print("\n   1. Yes, I am sure")
    print("   2. No, go back")

    while choice not in (1, 2):
        print("\nSelect an option (1-2): ", end="")

        # Get user input for user sure choice and handle invalid input
        try:
            choice = int(input())
        except ValueError:
            print("\nInvalid input. Please enter either 1 or 2.")
            continue
        match choice:
            case 1: # User is sure
                return True
            case 2: # User is not sure
                return False
            case _:
                print("\nInvalid choice. Please select a valid option.")


# Function that handles menu of what to do when generating items
def LootMenu(category):
    choice = 0
    saved = False # Whether the current item has been saved

    # If the category is random, choose random. Otherwise, use the selected category
    lootCategory = random.choice(CATEGORIES) if category == "Random" else category

    GeneratedLootHeader() # Display the generated loot header

    # Generate the loot and get its traits
    name, rarity, statType, stat, description, durability, trait = GenerateLoot(lootCategory)
    LootSummary(name, lootCategory, rarity, stat, statType, durability) # Display a summary

    while choice not in (4, 5):
        LootOptions(saved, category) # Display the loot options menu

        # Get user input for the loot options choice and handle invalid input
        try:
            choice = int(input())
        except ValueError:
            print("\nInvalid input. Please enter a number between 1 and 5.")
            continue

        match choice:
            case 1: # View description
                ViewDescription(name, lootCategory, rarity, stat, statType, durability, trait, description)

            case 2: # Save item
                # If item is already saved, check if the user is sure
                if saved:
                    message = "This item has already been saved. Are you sure you want to save it again? This will create another copy."
                    sure = checkSure(message)
                    if not sure:
                        continue

                # Save item
                success = SaveLoot(name, lootCategory, rarity, stat, statType, durability, trait, description)

                # If saved successfully
                if (success):
                    print(f"Item '{name}' saved!")
                    saved = True

            case 3: # Generate another
                if not saved:
                    message = "Item not saved, are you certain you want to delete this item and generate another?"
                    sure = checkSure(message)
                    if not sure:
                        choice = 0
                        continue

                lootCategory = random.choice(CATEGORIES) if category == "Random" else category

                name, rarity, statType, stat, description, durability, trait = GenerateLoot(lootCategory)
                LootSummary(name, lootCategory, rarity, stat, statType, durability)
                saved = False

            case 4: # Return to categories menu
                # If item is not saved, check if the user is sure
                if not saved:
                    message = "Item not saved, are you certain you want to delete this item and choose another category?"
                    sure = checkSure(message)
                    if not sure:
                        choice = 0
                        continue
    
                return "Category"

            case 5: # Return to Main Menu
                # If item is not saved, check if the user is sure
                if not saved:
                    message = "Item not saved, are you certain you want to delete this item and return to the Main Menu?"
                    sure = checkSure(message)
                    if not sure:
                        choice = 0
                        continue

                MainMenuHeader() # Display the main menu header again after returning from loot menu
                return "Main"

            case _: # Handle invalid loot option choice
                print("\nInvalid choice. Please select a valid option.")


# Display all items in a list with keys
def DisplayAllItems(items):
    # If there are no items, say so
    if len(items) == 0:
        print("\nNo items are saved.")

    # If there are items, display them
    else:
        for key, item in items.items():
            print(f"\n               --- Item {key} ---\n")
            LootSummary(
                item['name'],
                item['category'],
                item['rarity'],
                item['stat'],
                item['statType'],
                item['durability'
            ])


# Function that displays menu for viewing saved items
def SavedItems():
    option = 0

    print("\n--------------------------------------------\n")
    print("                Saved Items")
    print("\n--------------------------------------------")

    # Attempt to get items from the Runtime Database microservice
    items = CallMicroservice(DatabaseURL, "Runtime Database")

    # If there was an error getting the items, return to the main menu
    if items is None:
        return

    # Display all items
    DisplayAllItems(items)

    while (1):
        # Display the item menu options
        ItemMenu()

        # Get user input for the menu choice and handle invalid input
        try:
            option = int(input())
        except ValueError:
            print("\nInvalid input. Please enter a number 1-3.")
            continue

        # Match users option to menu option
        match option:
            case 1: # View description
                key = CheckKey(items, "examine")
                if (key == "0"):
                    continue
                else:
                    ViewDescription(
                        items[key]['name'],
                        items[key]['category'],
                        items[key]['rarity'],
                        items[key]['stat'],
                        items[key]['statType'],
                        items[key]['durability'],
                        items[key]['trait'],
                        items[key]['description'
                    ])

                    # Display all items again
                    DisplayAllItems(items)

            case 2: # Delete an item
                key = CheckKey(items, "delete")
                if (key == "0"):
                    continue
                else:
                    LootSummary(
                        items[key]['name'],
                        items[key]['category'],
                        items[key]['rarity'],
                        items[key]['stat'],
                        items[key]['statType'],
                        items[key]['durability'
                    ])
                    sure = checkSure("Are you sure you want to delete this item?")
                    print('\n')
                    if sure:
                        DeleteLoot(key)
                        return
                    else:
                        option = 0
                        continue

            case 3: # Sort items
                sortedItems = GetSortChoice(items)
                if sortedItems == None:
                    continue
                DisplayAllItems(sortedItems)

            case 4: # Search for an item by key
                validItems = SearchLoot(items, "key","exact")
                DisplayAllItems(validItems)

            case 5: # Search for an item by name
                validItems = SearchLoot(items, "name", "include")
                DisplayAllItems(validItems)

            case 6: # Return to main menu
                return


# Search for loot specified
def SearchLoot(items, trait, type):
    while(1):
        if trait == "key":
            choice = CheckKey(items, "search")
            if choice == 0:
                return 0

        else:   
            print(f"\nEnter the {trait} you would like to search for: ", end="")        
            choice = input()

        return CallMicroservice(
            f"{SearchURL}/{type}",
            "Data Searcher",
            jsonData={
                "items": items,
                "trait": trait,
                "search": choice
                },
            method="POST")


# Get the choice for which order to sort by and return the choice
def GetOrderChoice():
    while(1):
        print("\nChoose the order to sort by:\n")
        print("   1. Ascending")
        print("   2. Descending\n")

        print("Select an option (1-2): ", end="")

        try:
            order = int(input())
        except ValueError:
            print("\nInvalid input. Please enter a number between 1 and 2.")
            continue

        if order not in (1, 2):
            print("\nInvalid choice. Please select a valid option.")
            continue

        return order


# Get the choice for which category to sort by and return the choice
def GetSortChoice(items):
    while(1):
        SortItemsOptions()

        try:
            choice = int(input())
        except ValueError:
            print("\nInvalid input. Please enter a number between 1 and 7.")
            continue

        if choice not in range(1, 8):
            print("\nInvalid choice. Please select a valid option.")
            continue

        if choice != 7:
            order = GetOrderChoice()

        match choice:
            case 1:
                return SortItems(items, "key", order)
            case 2:
                return SortItems(items, "name", order)
            case 3:
                return SortItems(items, "category", order)
            case 4:
                return SortItems(items, "rarity", order)
            case 5:
                return SortItems(items, "stat", order)
            case 6:
                return SortItems(items, "durability", order)
            case 7:
                return None
            case _:
                print("\nInvalid choice. Please select a valid option.")


# Display menu for sorting items by different criteria
def SortItemsOptions():
    print("\n--------------------------------------------\n")

    print("Choose a category to sort by:\n")
    print("   1. Sort by Key")
    print("   2. Sort by Name")
    print("   3. Sort by Category")
    print("   4. Sort by Rarity")
    print("   5. Sort by Stat")
    print("   6. Sort by Durability")
    print("   7. Return to Saved Items Menu\n")

    print("Select an option (1-7): ", end="")


# Sort items by a given key and order, and return the sorted items
def SortItems(items, sortBy, order):
    order = "asc" if order == 1 else "desc"
    route = "custom" if sortBy == "rarity" else "trait"

    # Convert dictionary into a list for the Data Sorter
    itemList = [
        {"key": key, "value": value}
        for key, value in items.items()
    ]

    jsonData = {
        "items": itemList,
        "trait": sortBy,
        "order": order
    }

    if sortBy == "rarity":
        jsonData["customOrder"] = RARITIES

    sortedItems = CallMicroservice(
        f"{SortURL}/{route}",
        "Data Sorter",
        jsonData=jsonData,
        method="POST"
    )

    if sortedItems is None:
        return None

    # Convert the sorted list back into a dictionary
    return {
        item["key"]: item["value"]
        for item in sortedItems
    }


# Get an input from the user and check to make sure it's a valid key or 0
def CheckKey(items, command):
    while(1):
        # Get option from user
        print(f"\nPlease enter the key of the item you would like to {command}, or 0 to go back: ", end="")
        try:
            key = str(input())
        except ValueError:
            print("\nInvalid input. Please enter a valid key.")
            continue

        # If a valid option
        if (key == "0") or (key in items):
            return key

        # If not a valid option
        else:
            print("\nInvalid input. Please enter a valid key.")


# Display options for the item menu
def ItemMenu():
    print("\n--------------------------------------------\n")

    print("   1. View an item's description")
    print("   2. Delete an item")
    print("   3. Sort items")
    print("   4. Search for an item by key")
    print("   5. Search for an item by name")
    print("   6. Return to Main Menu\n")

    print("Select an option (1-6): ", end="")

    
# Function that saves item to a JSON file
def SaveLoot(name, category, rarity, stat, statType, durability, trait, description):
    global currKey

    newLoot = {
        "name": name,
        "category": category,
        "rarity": rarity,
        "stat": stat,
        "statType": statType,
        "durability": durability,
        "trait": trait,
        "description": description
    }

    # Send save request
    response = CallMicroservice(DatabaseURL,
                                   "Runtime Database",
                                   jsonData=({"key": currKey, "value": newLoot}),
                                   method="POST")

    if response is None:
        print("\nCould not connect to the Runtime Database microservice.")
        return False

    # If successful, return success
    else:
        print(f"\nSave successful with item ID {currKey}.")

        currKey += 1

        return True    


# Delete a given key from the database
def DeleteLoot(key):
    response = CallMicroservice(f"{DatabaseURL}/{key}",
                                "Runtime Database",
                                method="DELETE")
    if response is None:
        print(f"\nCould not connect to the Runtime Database microservice.")
        return False
    else:
        print(f"\nDeletion of item {key} successful.")


# Function that handles the menu input validation for choosing a category
def CategoryMenu():
    categoryChoice = 0
    menuReturn = ""

    # Loop until user chooses to exit
    while categoryChoice != 5:
        ChooseCategory()

        # Get user input for the category choice and handle invalid input
        try:
            categoryChoice = int(input())
        except ValueError:
            print("\nInvalid input. Please enter a number between 1 and 5.")
            continue

        match categoryChoice:
            case 1:
                menuReturn = LootMenu("Weapon")
            case 2:
                menuReturn = LootMenu("Armor")
            case 3:
                menuReturn = LootMenu("Accessory")
            case 4:
                menuReturn = LootMenu("Random")
            case 5: # Return to Main Menu
                MainMenuHeader()
                return
            case _:
                print("\nInvalid choice. Please select a valid option.")

        if menuReturn == "Main":
            return


# Terminate still running servers
def TerminateServers():
    for process in servers:
        if process is not None and process.poll() is None:
            process.terminate()
            process.wait()


# Get info from a microservice server
def CallMicroservice(URL, serviceName, jsonData=None, method="GET"):
    try:
        if method == "GET":
            response = requests.get(URL, json=jsonData, timeout=5)
        elif method == "POST":
            response = requests.post(URL, json=jsonData, timeout=5)
        elif method == "DELETE":
            response = requests.delete(URL, json=jsonData, timeout=5)
        else:
            print(f"\nInvalid request method: {method}")
            return None

    except requests.exceptions.ConnectionError:
        print(f"\nCould not connect to the {serviceName} microservice.")
        return None
    except requests.exceptions.Timeout:
        print(f"\n{serviceName} microservice timed out.")
        return None

    # Get response data
    try:
        data = response.json()
    except requests.exceptions.JSONDecodeError:
        print(f"\nInvalid response from {serviceName} microservice.")
        return None

    # Check for errors
    if not isinstance(data, dict) or not data.get("success"):
        error = data.get("error", "Unknown error") if isinstance(data, dict) else "Invalid response format"
        print(f"\nErrored with status code: {response.status_code}. Reason: {error}")
        return None

    if "data" in data:
        return data.get("data")
    return True


# Main function to run the loot generator program
def main():
    mainMenuChoice = 0

    MainMenuHeader() # Display the main menu header

    # Loop to keep the program running until the user chooses to exit
    while mainMenuChoice != 4:
        MainMenu() # Display the main menu options
        menuReturn = ""

        # Get user input for the main menu choice and handle invalid input
        try:
            mainMenuChoice = int(input())
        except ValueError:
            print("\nInvalid input. Please enter a number between 1 and 4.")
            continue

        match mainMenuChoice:
            case 1: # Choose a category
                CategoryMenu()

            case 2: # Generate random loot
                menuReturn = LootMenu("Random")
                if menuReturn == "Category":
                    CategoryMenu()

            case 3: # View saved items
                SavedItems()

            case 4: # Exit the program
                pass

            case _: # Handle invalid menu choice
                print("\nInvalid choice. Please select a valid option.")

    print("\nThank you for using this loot generator. Goodbye!\n")

    TerminateServers() # Terminate any still running servers before exiting
        

# Entry point of the program and start the servers
if __name__ == "__main__":
    databaseProcess = None

    try:
        print("\nStarting microservice servers, please wait...\n")
        
        databaseProcess = subprocess.Popen(
            ["node", "RuntimeDb.js"],
            cwd=DatabaseDir
        )
        searchProcess = subprocess.Popen(
            [sys.executable, str(SearchMS)],
            cwd=SearchMS.parent
        )
        sortProcess = subprocess.Popen(
            [sys.executable, str(SortMS)],
            cwd=SortMS.parent
        )
        weightSelectProcess = subprocess.Popen(
            [sys.executable, str(WeightSelectMS)],
            cwd=WeightSelectMS.parent
        )

        time.sleep(0.5)
        print(". . .\n")
        time.sleep(0.5)
        print(". . .\n")
        time.sleep(0.5)
        print(". . .\n")
        time.sleep(0.5)

        servers.append(databaseProcess)
        servers.append(searchProcess)
        servers.append(sortProcess)
        servers.append(weightSelectProcess)

        # Check whether Node.js exited during startup
        for process in servers:
            if process.poll() is not None:
                raise RuntimeError(f"Microservice server {process.args[0]} failed to start.")

        main()

    except (FileNotFoundError, RuntimeError) as error:
        print(f"Could not start database microservice: {error}")
        exit(1)

    finally:
        TerminateServers()


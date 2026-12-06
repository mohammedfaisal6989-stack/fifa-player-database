import csv
import statistics

players = []

with open("../data/raw/players.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        players.append({
            "name": row["name"],
            "club": row["club"],
            "rating": int(row["rating"])
        })

ratings = [player["rating"] for player in players]

print("\n===== FIFA PLAYER DATABASE =====")
print("Total Players:", len(players))
print("Average Rating:", round(statistics.mean(ratings), 2))
print("Highest Rating:", max(ratings))
print("Lowest Rating:", min(ratings))

while True:

    print("\n1. Search Player")
    print("2. Search Club")
    print("3. Show Top Players")
    print("4. Exit")

    choice = input("\nChoose option: ")

    if choice == "1":

        name = input("Enter player name: ")

        found = False

        for player in players:

            if player["name"].lower() == name.lower():

                print("\nPlayer Found")
                print("Name:", player["name"])
                print("Club:", player["club"])
                print("Rating:", player["rating"])

                found = True

        if not found:
            print("Player not found")

    elif choice == "2":

        club = input("Enter club name: ")

        found = False

        print()

        for player in players:

            if player["club"].lower() == club.lower():

                print(player["name"], "-", player["rating"])

                found = True

        if not found:
            print("No players found")

    elif choice == "3":

        top_players = sorted(
            players,
            key=lambda x: x["rating"],
            reverse=True
        )

        print("\nTop Players")

        for player in top_players:

            print(player["name"], "-", player["rating"])

    elif choice == "4":

        print("Program Ended")
        break

    else:
        print("Invalid option")

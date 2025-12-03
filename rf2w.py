
import os
import xml.etree.ElementTree as ET
import re
from collections import Counter
import argparse
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend


def count_trackcourse_values(directory, username, year):
    # Regex pattern to match files with the format 2024_12_07_11_38_44-39R1.xml
    pattern = "^" + str(year) + r"_\d{2}_\d{2}_\d{2}_\d{2}_\d{2}-\d{2}R\d\.xml$"
    file_pattern = re.compile(pattern)
    # Dictionary to count occurrences of each TrackCourse value
    trackcourse_counter = Counter()
    trackcoursecar_counter = Counter()
    car_counter = Counter()
    raced_against= Counter()
    total_races = 0
    qual_position = Counter()
    race_position= Counter()

    # Loop through files in the specified directory
    for filename in os.listdir(directory):
        if file_pattern.match(filename):
            file_path = os.path.join(directory, filename)

            try:
                # Parse the XML file
                tree = ET.parse(file_path)
                root = tree.getroot()

                race_results = root.find('RaceResults/Race')

                # Count the number of <Driver> nodes inside <RaceResults>
                drivers_in_this_race = race_results.findall('Driver')
                driver_count = len(drivers_in_this_race)
                settings_node = root.find("./RaceResults/Setting")
                if settings_node is not None and settings_node.text.strip() == "Multiplayer" and driver_count > 4:
                    for driver in drivers_in_this_race:
                        driver_name = driver.find('Name')
                        if driver_name.text.strip() == username:
                            car_type = driver.find('CarType')
                            car_class= driver.find('CarClass')
                            car_counter[car_type.text.strip() + car_class.text.strip()] += 1
                            track = root.find("./RaceResults/TrackCourse")
                            trackcoursecar_counter[car_type.text.strip() + car_class.text.strip() + " : " + track.text.strip()] += 1
                            qual = driver.find("GridPos")
                            pos = driver.find("Position")
                            qual_position[qual.text.strip()] += 1
                            race_position[pos.text.strip()] += 1
                        else:
                            raced_against[driver_name.text.strip()] += 1
                    # Find top-level TrackCourse elements and count their values
                    for trackcourse in root.findall("./RaceResults/TrackCourse"):
                        if trackcourse.text:
                            trackcourse_counter[trackcourse.text.strip()] += 1
                            total_races += 1

            except ET.ParseError:
                print(f"Warning: Could not parse XML file {filename}")

    return trackcourse_counter, car_counter, trackcoursecar_counter, raced_against, total_races, qual_position, race_position


def top_n(counter, n):
    top = counter.most_common()[0: min(len(counter),n)]
    return top

def position(pos, qual, n):
    for i in range(0,n):
        I = i+1
        print(f"You qualified in position {I} {qual[str(I)]} times")
        print(f"You finished in position {I} {pos[str(I)]} times")


def create_visualization(trackcourse_counts, car_counts, combo_count, raced_against, total_races, qual_position, race_position, year):
    # Create figure with subplots
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle('rFactor 2 / LMU, {} Wrapped'.format(year), fontsize=20, fontweight='bold')
    
    # Plot 1: Top tracks
    top_tracks = top_n(trackcourse_counts, 5)
    tracks, counts = zip(*top_tracks) if top_tracks else ([], [])
    axes[0, 0].barh(range(len(tracks)), counts, color='skyblue')
    axes[0, 0].set_yticks(range(len(tracks)))
    axes[0, 0].set_yticklabels(tracks)
    axes[0, 0].set_xlabel('Number of Races')
    axes[0, 0].set_title('Top Tracks')
    axes[0, 0].invert_yaxis()
    
    # Plot 2: Top cars
    top_cars = top_n(car_counts, 5)
    cars, counts = zip(*top_cars) if top_cars else ([], [])
    axes[0, 1].barh(range(len(cars)), counts, color='lightcoral')
    axes[0, 1].set_yticks(range(len(cars)))
    axes[0, 1].set_yticklabels(cars)
    axes[0, 1].set_xlabel('Number of Races')
    axes[0, 1].set_title('Top Cars')
    axes[0, 1].invert_yaxis()
    
    # Plot 3: Top car-track combos
    top_combos = top_n(combo_count, 5)
    combos, counts = zip(*top_combos) if top_combos else ([], [])
    axes[0, 2].barh(range(len(combos)), counts, color='lightgreen')
    axes[0, 2].set_yticks(range(len(combos)))
    axes[0, 2].set_yticklabels(combos)
    axes[0, 2].set_xlabel('Number of Races')
    axes[0, 2].set_title('Top Car-Track Combos')
    axes[0, 2].invert_yaxis()
    
    # Plot 4: Top opponents
    top_opponents = top_n(raced_against, 5)
    opponents, counts = zip(*top_opponents) if top_opponents else ([], [])
    axes[1, 0].barh(range(len(opponents)), counts, color='gold')
    axes[1, 0].set_yticks(range(len(opponents)))
    axes[1, 0].set_yticklabels(opponents)
    axes[1, 0].set_xlabel('Number of Races')
    axes[1, 0].set_title('Top Opponents')
    axes[1, 0].invert_yaxis()
    
    # Plot 5: Qualifying positions
    qual_positions = [qual_position.get(str(i), 0) for i in range(1, 4)]
    axes[1, 1].bar(range(1, 4), qual_positions, color='orange')
    axes[1, 1].set_xlabel('Qualifying Position')
    axes[1, 1].set_ylabel('Number of Races')
    axes[1, 1].set_title('Qualifying Positions')
    axes[1, 1].set_xticks(range(1, 4))
    
    # Plot 6: Race positions
    race_positions = [race_position.get(str(i), 0) for i in range(1, 4)]
    axes[1, 2].bar(range(1, 4), race_positions, color='purple')
    axes[1, 2].set_xlabel('Race Position')
    axes[1, 2].set_ylabel('Number of Races')
    axes[1, 2].set_title('Race Positions')
    axes[1, 2].set_xticks(range(1, 4))
    
    # Add total races text
    fig.text(0.5, 0.02, f'Total races with >4 opponents: {total_races}', 
             ha='center', va='bottom', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.subplots_adjust(bottom=0.08)
    plt.savefig('rfactor2_wrapped.png', dpi=300, bbox_inches='tight')
    plt.close()


def main():
    parser = argparse.ArgumentParser(description='Analyze rFactor 2/LMU race logs')
    parser.add_argument('--dir', required=True, help='Directory containing the XML log files')
    parser.add_argument('--user', required=True, help='Username to analyze')
    parser.add_argument('--year', type=int, required=True, help='Year of the logs')

    args = parser.parse_args()

    directory_path = args.dir
    username = args.user
    year = args.year

    # Get the count of TrackCourse occurrences
    trackcourse_counts, car_counts, combo_count, raced_against, total_races, qual_position, race_position = count_trackcourse_values(directory_path, username, year)

    print(f"This is your rFactor 2/LMU, {year} wrapped")
    print(f"You took part in {total_races} online races with over four opponents")
    print("Your top five tracks from these races were:")
    for item in top_n(trackcourse_counts,5):
        print(f"  {item[0]}: {item[1]}")
    print("Your top five cars from these races were:")
    for item in top_n(car_counts,5):
        print(f"  {item[0]}: {item[1]}")
    print("Your top five cars track combos from these races were:")
    for item in top_n(combo_count,5):
        print(f"  {item[0]}: {item[1]}")
    print("Your top five opponents from these races were:")
    for item in top_n(raced_against,5):
        print(f"  {item[0]}: {item[1]}")
    print("Your qualifying and race positions were:")
    position(race_position, qual_position, 3)
    
    # Create visualization
    create_visualization(trackcourse_counts, car_counts, combo_count, raced_against, total_races, qual_position, race_position, year)
    print("Visualization saved as rfactor2_wrapped.png")

if __name__ == "__main__":
    main()

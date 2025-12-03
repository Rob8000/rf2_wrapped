import os
import xml.etree.ElementTree as ET
import re
from collections import Counter
import argparse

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

    print(f"This is your rFactor 2, {year} wrapped")
    print(f"You took part in {total_races} online races with over four opponents")
    print("Your top five tracks from these races were:")
    print(top_n(trackcourse_counts,5))
    print("Your top five cars from these races were:")
    print(top_n(car_counts,5))
    print("Your top five cars track combos from these races were:")
    print(top_n(combo_count,5))
    print("Your top five opponents from these races were:")
    print(top_n(raced_against,5))
    position(race_position, qual_position, 3)

if __name__ == "__main__":
    main()

import argparse
from bs4 import BeautifulSoup
from dataclasses import dataclass, asdict
from typing import List, Optional
import requests
import pandas as pd
import os

@dataclass
class Place:
    name: str = ""
    address: str = ""
    website: str = ""
    phone_number: str = ""
    reviews_count: Optional[int] = None
    reviews_average: Optional[float] = None
    introduction: str = ""


def single_scrapping(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; MyScraper/1.0;)"
    }
    place_ = Place()
    res = requests.get(url=url, headers=headers, timeout=10)
    single_soup = BeautifulSoup(res.text, "lxml")
    name = single_soup.find("h1", class_="DUwDvf")
    return single_soup
    

def scrape_places(template):
    soup = BeautifulSoup(template, "html.parser")
    all_places = soup.find_all("div", class_="Nv2PK")
    print("Total locations: ", len(all_places))
    places_list: List[Place] = []
    for idx, place in enumerate(all_places, start=1):
        try:
            # single_place_url = place.find("a", class_="hfpxzc")["href"]
            # # print("single_place_url: ", single_place_url)
            # print(single_scrapping(single_place_url))
            # break
            
            name = place.find("div", class_="qBF1Pd")
            website = place.find("a", class_="lcr4fd")
            phone_number = place.find("span", class_="UsdlK")
            reviews_count = place.find("span", class_="UY7F9")
            reviews_average = place.find("span", class_="MW4etd")
            
            if not name.text and phone_number.text:
                raise Exception("Name & Phone number not found!")
            else:
                place_ = Place()
                place_.name = name.text if name else None
                place_.address = ""
                place_.website = website["href"] if website else None
                place_.phone_number = phone_number.text if phone_number else None
                place_.reviews_count = reviews_count.text if reviews_count else None
                place_.reviews_average = reviews_average.text if reviews_average else None
                place_.introduction = ""
            
            # Add New Object in places list!---------------------------
            places_list.append(place_)
        except Exception as e:
            print(f"Something wrong to Scrapping no.#{idx} ({place_.name}): ", str(e))
    return places_list

def save_places_to_csv(places: List[Place], output_path: str = "result.csv", append: bool = False):
    df = pd.DataFrame([asdict(place) for place in places])
    if not df.empty:
        for column in df.columns:
            if df[column].nunique() == 1:
                df.drop(column, axis=1, inplace=True)
        file_exists = os.path.isfile(output_path)
        mode = "a" if append else "w"
        header = not (append and file_exists)
        df.to_csv(output_path, index=False, mode=mode, header=header)
        print(f"Saved {len(df)} places to {output_path} (append={append})")
    else:
        print("No data to save. DataFrame is empty.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-s", "--output", type=str, default="result.csv", help="Output CSV File Path")
    parser.add_argument("--append", action="store_true", help="Append results to the output file instead of overwriting")
    parser.add_argument("-tp", "--html_template", type=str, default="template.html", help="Template csv file path")
    
    args = parser.parse_args()
    output_path = args.output
    append = args.append
    try:
        template_path = args.html_template
        with open(template_path, "rb") as tm:
            template_bytes = tm.read()
        template = template_bytes
        places = scrape_places(template)
        save_places_to_csv(places, output_path, append=append)
    except Exception as e:
        print("Template Problem: ", str(e))

    
    return True

if __name__ ==  "__main__":
    main()
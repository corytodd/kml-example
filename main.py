import argparse
import requests
import tempfile
import xml.etree.ElementTree as ET


def main():
    parser = argparse.ArgumentParser(
        description="Process an XML file and extract specific elements."
    )
    parser.add_argument("input", help="Path to the input XML file or URL")
    args = parser.parse_args()

    source_data = args.input

    # Skip the if/else if you're just loading a local file
    if source_data.startswith("http://") or source_data.startswith("https://"):
        response = requests.get(source_data)
        response.raise_for_status()
        with tempfile.NamedTemporaryFile(delete=True) as temp_file:
            temp_file.write(response.content)
            temp_file.flush()
            source_data = temp_file.name
            tree = ET.parse(source_data)
    else:
        # Does the heavy lifting of parsing the XML
        tree = ET.parse(source_data)

    # Starts at the <kml> root element
    root = tree.getroot()

    # The namespace describes the XML schema used in the file
    # we can use it to find elements very easily without worrying about prefixes and paths
    namespace = {"kml": "http://www.opengis.net/kml/2.2"}

    # Find all Placemark elements as described in the namespace
    # This returns a list of Element objects
    placemarks = root.findall(".//kml:Placemark", namespace)

    for placemark in placemarks:
        # Check if the styleUrl matches the one we're interested in
        # This is an attribute of the Placemark element and we can (1) check it exists and (2) get its text
        style_url = placemark.find(".//kml:styleUrl", namespace)
        if style_url is not None and style_url.text == "#transPurpleLineGreenPoly":
            # This is one or more comma-separated coordinate tuples
            coords = placemark.findall(".//kml:coordinates", namespace)
            for coord in coords:
                # Split on newlines
                for loc in coord.text.strip().split():
                    # Hacky way to parse out lat, lon, alt
                    # In a real app you'd want to do more error checking
                    parts = loc.strip().split(",")
                    parts = [float(p) for p in parts]
                    lat, lon, alt = parts
                    print(f"{lat=}, {lon=}, {alt=}")


if __name__ == "__main__":
    main()

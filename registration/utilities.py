from PIL import Image, ExifTags


def extract_exif_data(image_path):
    try:
        image = Image.open(image_path)
        exif = image._getexif()

        if not exif:
            return {}

        return {
            ExifTags.TAGS.get(tag_id): value
            for tag_id, value in exif.items()
        }

    except Exception as e:
        print(f"EXIF error: {e}")
        return {}


def get_gps_coordinates(exif_data):
    gps_info = exif_data.get("GPSInfo")

    if not gps_info:
        return None, None

    def convert_to_degrees(value):
        d, m, s = value
        return float(d) + float(m) / 60 + float(s) / 3600

    try:
        lat = convert_to_degrees(gps_info[2])
        if gps_info[1] != "N":
            lat = -lat

        lon = convert_to_degrees(gps_info[4])
        if gps_info[3] != "E":
            lon = -lon

        return lat, lon

    except Exception:
        return None, None